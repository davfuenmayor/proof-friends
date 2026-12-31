module ExcludedMiddle where

data Empty : Set where

Not : Set → Set
Not P = P → Empty

data Either (P Q : Set) : Set where
  left  : P → Either P Q
  right : Q → Either P Q

-- Can a refutation of excluded middle survive its own consequences?
irrefutable : (P : Set) → Not (Not (Either P (Not P)))
irrefutable P refute = refute (right notP)
  where
    notP : Not P
    notP p = refute (left p)

-- Which extra principle lets us remove the two negations?
excludedMiddle : ((Q : Set) → Not (Not Q) → Q) →
                 (P : Set) → Either P (Not P)
excludedMiddle eliminate P = eliminate (Either P (Not P)) (irrefutable P)
