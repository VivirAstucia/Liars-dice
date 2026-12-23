open! Core

type t = {
  player_id : int;
  mutable hand : Hand.t;
  mutable status : Player_status.t;
  desc : string;
}

let create ~player_id ~hand ~status ?(desc = "Player") () =
  { player_id; hand; status; desc }

let player_id player = player.player_id

let hand player = player.hand

let status player = player.status

let desc player = player.desc

let set_status player status = player.status <- status

let set_hand player hand = player.hand <- hand

let balance player = Hand.size player.hand

let get_bid () =
  printf "Enter bid (quantity face_num): %!";
  let quantity, face_num = Scanf.scanf "%d %d\n" (fun q f -> (q, f)) in
  let face = Die.from_int face_num in
  match face with
  | Some face -> Move.Bid (Bid.create ~quantity ~face)
  | None -> failwith "Invalid face number"

let get_bid player =
  (* temporary *)
  printf "Asking bid for player: %s\n%!" player.desc;
  printf "Current hand: %s\n%!" (Hand.to_string player.hand);
  let bid_or_call =
    printf "Enter 1 for bid or 2 for call %!";
    Scanf.scanf "%d\n" (fun x -> x)
  in
  match bid_or_call with
  | 1 -> get_bid ()
  | 2 -> Move.Call
  | _ -> failwith "Invalid input"

let to_string player =
  let hand_str = Hand.to_string player.hand in
  let status_str = Player_status.to_string player.status in
  Printf.sprintf "%s: %s, %s" player.desc hand_str status_str
