open! Core

type t = One | Two | Three | Four | Five | Six
[@@deriving compare, equal, enumerate]

val all_faces : t list

val to_int : t -> int

val from_int : int -> t Option.t

val roll : Random.State.t -> t
