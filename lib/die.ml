open! Core

type t = One | Two | Three | Four | Five | Six
[@@deriving compare, equal, enumerate]

let all_faces = [ One; Two; Three; Four; Five; Six ]

let to_int x =
  match x with
  | One -> 1
  | Two -> 2
  | Three -> 3
  | Four -> 4
  | Five -> 5
  | Six -> 6

let from_int x =
  match x with
  | 1 -> Some One
  | 2 -> Some Two
  | 3 -> Some Three
  | 4 -> Some Four
  | 5 -> Some Five
  | 6 -> Some Six
  | _ -> None

let roll rnd =
  let num = Random.State.int rnd 6 in
  match from_int (num + 1) with Some face -> face | None -> assert false
