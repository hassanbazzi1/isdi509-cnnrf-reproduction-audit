### T11 – P2: identical feature vectors with conflicting labels

| Dataset | Label | Records | Distinct feature vectors | Vectors with > 1 label | Records affected |
|---|---|---|---|---|---|
| KDD99 (de-duplicated) | binary | 1,074,992 | 1,074,974 | 9 | 0.00 % |
| KDD99 (de-duplicated) | family | 1,074,992 | 1,074,974 | 9 | 0.00 % |
| UNSW-NB15 partition (pooled) | binary | 257,673 | 153,684 | 414 | 0.68 % |
| UNSW-NB15 partition (pooled) | family | 257,673 | 153,684 | 2,445 | 15.68 % |

A record is affected when another record has exactly the same feature values but a different label. No classifier can be right on both, so these records bound the achievable accuracy and show that the labels (or the features) are not fully reliable.
