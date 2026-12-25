open! Core

type t

val create : ?seed:int -> no_of_players:int -> initial_balance:int -> player_paths:string list -> unit -> t
val new_random_state : seed:int -> t -> t
val active_players : t -> Player.t list

(* val start_round : t -> Player.t Sequence.t *)

(* val run_round : Player.t Sequence.t -> (int * Move.t) list *)

(* val finalize_round : t -> (int * Move.t) list -> t *)

val check_winner : t -> Player.t option
val run : t -> Player.t
(* returns the player who won *)
