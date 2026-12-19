open! Core

type t = {
  quantity : int;
  face : Die.t;
}

let create ~quantity ~face = {quantity; face}

let to_string {quantity; face} =
  let multi_string = match quantity with 1 -> "is" | _ -> "are" in
  "There " ^ multi_string ^ " atleast" ^ (Int.to_string quantity) ^ " " ^ (Die.to_int face |> Int.to_string)
