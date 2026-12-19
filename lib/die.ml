open! Core

type t = One | Two | Three | Four | Five | Six
[@@deriving compare, equal, enumerate]

let all_faces = [One; Two; Three; Four; Five; Six]

let to_int x = match x with
  |One -> 1
  |Two -> 2
  |Three -> 3
  |Four -> 4
  |Five -> 5
  |Six -> 6

let from_int x = match x with
  |1 -> One
  |2 -> Two
  |3 -> Three
  |4 -> Four
  |5 -> Five
  |6 -> Six
  |_ -> failwith "Face should be between 1 and 6"

let roll rnd =
  let num = Random.State.int rnd 6 in
  from_int (num+1)
