-- Adjudication of audit item I045 (verina_advanced_70, run 596907042082cf4e): the submitted body, verbatim,
-- with the precondition argument dropped (it is not used by the body). Run: lean I045_check.lean
def semiOrderedPermutation (nums : List Int) : Int :=
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    (pos1 - 1) + (n - 1 - posn)
  else
    (pos1 - 1) + (n - 1 - posn) + 1

-- Reference: moving 1 to the front takes pos1 swaps and n to the back n-1-posn swaps, one fewer if they cross.
def reference (nums : List Int) : Int :=
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  (pos1 : Int) + ((n : Int) - 1 - posn) - (if pos1 > posn then 1 else 0)

-- all permutations, by inserting each new element at every position (structural recursion)
def insertAll (x : Int) : List Int → List (List Int)
  | [] => [[x]]
  | y :: ys => (x :: y :: ys) :: (insertAll x ys).map (y :: ·)

def perms : List Int → List (List Int)
  | [] => [[]]
  | x :: xs => (perms xs).flatMap (insertAll x)

def allPerms (n : Nat) : List (List Int) := perms ((List.range n).map fun i => ((i + 1 : Nat) : Int))

#eval semiOrderedPermutation [1, 2, 3]   -- the flagged input; expected 0
#eval (List.range 7).map fun n =>
  let ps := allPerms (n + 1)
  (n + 1, ps.length, (ps.filter fun p => semiOrderedPermutation p != reference p).length)
