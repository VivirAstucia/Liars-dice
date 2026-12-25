open! Core

type t

val create :
  player_id:int ->
  hand:Hand.t ->
  status:Player_status.t ->
  ?desc:string ->
  exec_path:string ->
  unit ->
  t

val player_id : t -> int
val hand : t -> Hand.t
val status : t -> Player_status.t
val desc : t -> string
val set_status : t -> Player_status.t -> unit
val set_hand : t -> Hand.t -> unit
val get_bid : ?bids_seen:(int * Move.t) list -> t -> Move.t
val tell_result : t -> int -> unit
val shutdown : t -> unit
val to_string : t -> string
val balance : t -> int
