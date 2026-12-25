open! Core

let outranks (prev : Bid.t) (next : Bid.t) =
  match (prev.face, next.face) with
  | Die.One, x when not (Die.equal x Die.One) ->
      prev.quantity * 2 < next.quantity
  | x, Die.One when not (Die.equal x Die.One) ->
      prev.quantity < next.quantity * 2
  | _ ->
      next.Bid.quantity > prev.quantity
      || next.Bid.quantity = prev.quantity
         && Die.compare prev.face next.face < 0

let validate_move move ~last_bid =
  match move with
  | Move.Call -> (
      match last_bid with Some _ -> move | None -> failwith "no bid to call")
  | Move.Bid bid -> (
      if bid.quantity < 1 then failwith "quantity must be at least 1"
      else
        match last_bid with
        | None ->
            if Die.equal bid.face Die.One then failwith "first bid cannot be 1"
            else move
        | Some prev ->
            if outranks prev bid then move
            else failwith "bid must be higher than previous bid")

(* one is wild face *)
let true_count ~(face : Die.t) (pool : Die.t list) =
  let count f = List.count pool ~f:(fun d -> Die.equal d f) in
  if Die.equal face Die.One then count Die.One else count face + count Die.One

let evaluate_round ~(last_bid : Bid.t) ~caller_id ~last_bidder_id ~pool =
  let actual = true_count ~face:last_bid.Bid.face pool in
  if actual >= last_bid.Bid.quantity then (last_bidder_id, caller_id)
  else (caller_id, last_bidder_id)

let apply_results players ~winner_id ~loser_id =
  List.iter players ~f:(fun p ->
      if Int.equal (Player.player_id p) loser_id then (
        let hand = Hand.remove_die (Player.hand p) in
        Player.set_hand p hand;
        if Hand.size hand = 0 then Player.set_status p Player_status.Eliminated
          (* else if Int.equal (Player.player_id p) winner_id then *)
          (*   let hand = Hand.add_die Die.One (Player.hand p) in *)
          (*   Player.set_hand p hand *)))
