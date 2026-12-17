"""Version 1 reviewed fixtures, not a general-purpose language classifier."""
WRONG = '95% accuracy always means the model is overfitting'
SOUND = 'Accuracy can hide class imbalance. A model can predict every case as negative and miss all positive cases.'
FOLLOWUP_SOUND = 'Accuracy is misleading because the model misses all 5 positive cases.'
TRANSFER_SOUND = 'It misses all 20 faulty items. Majority-class accuracy does not prove overfitting; we need performance on unseen data.'
TRANSFER_WRONG = '90% accuracy always means the model is overfitting.'
COUNTEREXAMPLE = ('With 95 negative and 5 positive cases, predicting every case as negative gets 95 out of 100 cases right: '
                  '95% accuracy. It finds 0 of the 5 positive cases, so positive-class recall is 0/5 = 0%. '
                  'High accuracy alone does not establish overfitting; we need evidence about performance on unseen data.')
