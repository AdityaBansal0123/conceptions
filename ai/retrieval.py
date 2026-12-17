"""Local-only runtime retrieval. Heavy libraries are optional and lazily imported."""
import hashlib
import json
import os
import re
import time
import uuid
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse
from django.conf import settings
from pydantic import BaseModel, ConfigDict, Field

MODEL_ID = 'sentence-transformers/all-MiniLM-L6-v2'
QUERY_POLICY = 'accuracy-topics-v1'


def retrieval_query(question):
    """Small curriculum expansion tuned on development retrieval queries, not learner answers."""
    if re.search(r'\baccuracy\b', question, re.IGNORECASE):
        return question + '\nEvaluation concepts: accuracy, class imbalance, precision, recall.'
    return question


class RetrievalUnavailable(RuntimeError):
    pass


class Passage(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    id: str = Field(pattern=r'^cl-[a-z-]+-v[1-9][0-9]*$')
    topic: str = Field(min_length=1)
    version: int = Field(ge=1)
    source_url: str
    text: str = Field(min_length=20, max_length=1800)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def corpus():
    raw = (Path(settings.BASE_DIR) / 'knowledge/passages.json').read_bytes()
    passages = [Passage.model_validate(item).model_dump() for item in json.loads(raw)]
    if not passages or len({p['id'] for p in passages}) != len(passages):
        raise ValueError('Corpus must contain unique passage IDs')
    for passage in passages:
        url = urlparse(passage['source_url'])
        if url.scheme != 'https' or url.hostname not in {'scikit-learn.org', 'developers.google.com'}:
            raise ValueError('Unapproved corpus source URL')
        if not passage['id'].endswith(f"-v{passage['version']}"):
            raise ValueError('Passage ID/version mismatch')
    return passages, sha(raw)


def root_path():
    return Path(settings.CONCEPTLENS_INDEX_DIR).resolve()


def contained(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Index path escapes its local directory')
    return path


def build_index(download=False):
    import faiss
    import numpy as np
    import torch
    from sentence_transformers import SentenceTransformer
    from huggingface_hub import snapshot_download
    torch.set_num_threads(2)
    passages, corpus_hash = corpus()
    # Explicit build may download; runtime never does. The resolved snapshot SHA is recorded.
    snapshot = snapshot_download(MODEL_ID, local_files_only=not download,
        allow_patterns=['*.json', '*.txt', 'model.safetensors', '1_Pooling/*'])
    model = SentenceTransformer(snapshot, device='cpu', local_files_only=True)
    texts = [p['topic'] + ': ' + p['text'] for p in passages]
    if any(len(model.tokenizer.encode(text)) > model.max_seq_length for text in texts):
        raise ValueError('A passage exceeds the embedding model token limit')
    vectors = np.asarray(model.encode(texts, normalize_embeddings=True, show_progress_bar=False), dtype='float32')
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    root = root_path()
    build = root / uuid.uuid4().hex
    build.mkdir(parents=True)
    model.save(str(build / 'model'))
    faiss.write_index(index, str(build / 'index.faiss'))
    manifest = {'format_version': 1, 'model_id': MODEL_ID, 'model_revision': Path(snapshot).name,
        'corpus_hash': corpus_hash, 'dimension': vectors.shape[1], 'normalized': True,
        'passages': passages, 'index_hash': sha((build / 'index.faiss').read_bytes()),
        'model_files': {str(p.relative_to(build / 'model')): sha(p.read_bytes()) for p in (build / 'model').rglob('*') if p.is_file()}}
    raw = json.dumps(manifest, sort_keys=True, indent=2).encode()
    (build / 'manifest.json').write_bytes(raw)
    pointer = {'build': build.name, 'manifest_hash': sha(raw)}
    temporary = root / f'current-{uuid.uuid4().hex}.tmp'
    temporary.write_text(json.dumps(pointer), encoding='utf-8')
    os.replace(temporary, root / 'current.json')
    return {'passage_count': len(passages), 'manifest_hash': sha(raw), 'model_revision': manifest['model_revision'],
            'dimension': manifest['dimension'], 'build': build.name}


@lru_cache(maxsize=2)
def load_build(build_path, manifest_hash, corpus_hash):
    import faiss
    import torch
    from sentence_transformers import SentenceTransformer
    build = Path(build_path)
    raw = (build / 'manifest.json').read_bytes()
    if sha(raw) != manifest_hash:
        raise ValueError('Manifest checksum mismatch')
    manifest = json.loads(raw)
    current, _ = corpus()
    if manifest['corpus_hash'] != corpus_hash or manifest['passages'] != current:
        raise ValueError('Index is stale; rebuild after changing corpus')
    if manifest['format_version'] != 1 or not manifest['normalized']:
        raise ValueError('Unsupported index format')
    if sha((build / 'index.faiss').read_bytes()) != manifest['index_hash']:
        raise ValueError('Index checksum mismatch')
    model_root = build / 'model'
    for filename, expected in manifest['model_files'].items():
        if sha(contained(model_root, filename).read_bytes()) != expected:
            raise ValueError('Embedding model checksum mismatch')
    index = faiss.read_index(str(build / 'index.faiss'))
    if index.d != manifest['dimension'] or index.ntotal != len(current):
        raise ValueError('Index dimensions/count mismatch')
    torch.set_num_threads(2)
    model = SentenceTransformer(str(model_root), device='cpu', local_files_only=True)
    if model.get_embedding_dimension() != index.d:
        raise ValueError('Embedding/index dimension mismatch')
    return model, index, manifest


def retrieve(question, k=4):
    started = time.perf_counter()
    try:
        if not 1 <= k <= 6:
            raise ValueError('K must be between 1 and 6')
        root = root_path()
        pointer = json.loads((root / 'current.json').read_text(encoding='utf-8'))
        _, corpus_hash = corpus()
        model, index, manifest = load_build(str(contained(root, pointer['build'])), pointer['manifest_hash'], corpus_hash)
        import numpy as np
        query = retrieval_query(question)
        vector = np.asarray(model.encode([query], normalize_embeddings=True, show_progress_bar=False), dtype='float32')
        scores, positions = index.search(vector, min(k, index.ntotal))
        passages = [{**manifest['passages'][int(position)], 'score': float(score)}
                    for score, position in zip(scores[0], positions[0]) if position >= 0]
        return passages, {'status': 'retrieved', 'question': question, 'query': query, 'query_policy': QUERY_POLICY,
            'k': k, 'corpus_hash': corpus_hash,
            'manifest_hash': pointer['manifest_hash'], 'model_id': manifest['model_id'],
            'model_revision': manifest['model_revision'], 'latency_ms': round((time.perf_counter() - started) * 1000, 2)}
    except Exception as exc:
        raise RetrievalUnavailable('Local retrieval unavailable; build or repair the index.') from exc
