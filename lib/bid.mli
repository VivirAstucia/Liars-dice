open! Core

type t = {
  quantity : int;
  face : Die.t;
}

val create : quantity:int -> face:Die.t -> t

val to_string : t -> string
