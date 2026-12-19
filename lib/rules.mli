open! Core

val outranks : Bid.t -> Bid.t -> bool

val validate_move : Move.t -> last_bid:Bid.t option -> Move.t

val true_count : face:Die.t -> Die.t list -> int

val evaluate_round :
     last_bid:Bid.t
  -> caller_id:int
  -> last_bidder_id:int
  -> pool:Die.t list
  -> int * int

val apply_results : Player.t list -> winner_id:int -> loser_id:int -> unit
