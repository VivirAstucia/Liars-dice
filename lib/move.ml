open! Core

type t = Bid of Bid.t | Call

let to_string move =
  match move with Bid bid -> Bid.to_string bid | Call -> "call"
