open! Core

type t =
  | Bid of Bid.t
  | Call

val to_string : t -> string
