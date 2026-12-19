open! Core

type t

val create : Random.State.t -> int -> t

val add_die : Die.t -> t -> t

val remove_die : t -> t

val size : t -> int

val count_face : t -> Die.t -> int

val to_string : t -> string

val to_list : t -> Die.t list
