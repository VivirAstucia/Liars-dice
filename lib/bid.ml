open! Core

type t = { quantity : int; face : Die.t }

let create ~quantity ~face = { quantity; face }

let to_string { quantity; face } =
  Printf.sprintf "bid:%d:%d" quantity (Die.to_int face)
