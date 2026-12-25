open! Core

type t = { players : Player.t list; rnd : Random.State.t }

let create ?(seed = 42) ~no_of_players ~initial_balance ~player_paths () =
  let rnd = Random.State.make [| seed |] in
  let players =
    List.mapi player_paths ~f:(fun idx path ->
        Player.create ~player_id:idx
          ~hand:(Hand.create rnd initial_balance)
          ~status:Player_status.Active
          ~desc:(Printf.sprintf "Player %d" (idx + 1))
          ~exec_path:path
          ())
  in
  { players; rnd }

let new_random_state ~seed game =
  { game with rnd = Random.State.make [| seed |] }

let active_players game =
  List.filter game.players ~f:(fun p ->
      Player_status.equal (Player.status p) Player_status.Active)

let start_round game =
  let active_players = active_players game in
  let rec set_new_hand players =
    match players with
    | x :: xs ->
        Player.set_hand x (Hand.create game.rnd (Player.balance x));
        set_new_hand xs
    | [] -> ()
  in
  set_new_hand active_players;
  Sequence.cycle_list_exn active_players

let get_last_bid bids_seen =
  List.find_map bids_seen ~f:(fun (_, move) ->
      match move with Move.Bid bid -> Some bid | Move.Call -> None)

let pool game =
  List.concat_map (active_players game) ~f:(fun p ->
      Hand.to_list (Player.hand p))

let run_round players_cycle =
  let starting_bidder, players_cycle =
    Option.value_exn (Sequence.next players_cycle)
  in
  let bids_seen =
    [
      ( Player.player_id starting_bidder,
        Rules.validate_move (Player.get_bid starting_bidder ~bids_seen:[]) ~last_bid:None );
    ]
  in

  let rec round_loop bids_seen players_cycle =
    let current_player, players_cycle =
      Option.value_exn (Sequence.next players_cycle)
    in
    let move =
      Rules.validate_move
        (Player.get_bid current_player ~bids_seen)
        ~last_bid:(get_last_bid bids_seen)
    in
    let bids_seen = (Player.player_id current_player, move) :: bids_seen in
    match move with
    | Move.Call -> bids_seen
    | Move.Bid _ -> round_loop bids_seen players_cycle
  in
  round_loop bids_seen players_cycle

let finalize_round game round_bids =
  let caller_id, _ = List.hd_exn round_bids in
  let last_bidder_id, last_bid =
    match
      List.find_exn round_bids ~f:(fun (_, move) ->
          match move with Move.Bid _ -> true | Move.Call -> false)
    with
    | id, Move.Bid bid -> (id, bid)
    | _, Move.Call -> failwith "unreachable"
  in
  let winner_id, loser_id =
    Rules.evaluate_round ~last_bid ~caller_id ~last_bidder_id ~pool:(pool game)
  in
  (* printf "winner = %d, loser = %d\n\n" winner_id loser_id; *)
  Rules.apply_results game.players ~winner_id ~loser_id;
  game

let check_winner game =
  match active_players game with [ w ] -> Some w | _ -> None

let rec run game =
  match check_winner game with
  | Some w ->
      List.iter game.players ~f:Player.shutdown;
      w
  | None ->
      let game = start_round game |> run_round |> finalize_round game in
      run game
