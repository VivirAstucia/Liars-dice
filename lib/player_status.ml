open! Core

type t =
  | Active
  | Eliminated
  [@@deriving equal]

let to_string state = match state with
  | Active -> "Active"
  | Eliminated -> "Eliminated"
