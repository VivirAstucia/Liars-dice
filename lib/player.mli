open! Core

type t

val create :
  player_id:int ->
  hand:Hand.t ->
  status:Player_status.t ->
  ?desc:string ->
  unit ->
  t

val player_id : t -> int
val hand : t -> Hand.t
val status : t -> Player_status.t
val desc : t -> string
val set_status : t -> Player_status.t -> unit
val set_hand : t -> Hand.t -> unit
val get_bid : t -> Move.t
val to_string : t -> string
val balance : t -> int
