open! Core

type t = {
  player_id : int;
  mutable hand : Hand.t;
  mutable status : Player_status.t;
  desc : string;
  exec_path : string;
  out_ch : Out_channel.t;
  in_ch : In_channel.t;
  pid : Pid.t;
}

let spawn exec_path =
  let r1, w1 = Core_unix.pipe ~close_on_exec:true () in
  let r2, w2 = Core_unix.pipe ~close_on_exec:true () in
  let { Core_unix.Pid_with_generated_fds.pid; _ } =
    Core_unix.create_process_with_fds ~prog:exec_path ~args:[ exec_path ]
      ~stdin:(Use_this r1) ~stdout:(Use_this w2)
      ~stderr:(Use_this Core_unix.stderr) ()
  in
  Core_unix.close r1;
  Core_unix.close w2;
  (Core_unix.out_channel_of_descr w1, Core_unix.in_channel_of_descr r2, pid)

let send player line =
  eprintf "[engine->%s] %s\n%!" player.desc line;
  Out_channel.output_string player.out_ch (line ^ "\n");
  Out_channel.flush player.out_ch

let read_reply player =
  match In_channel.input_line player.in_ch with
  | None -> failwithf "didn't get response from %s" player.desc ()
  | Some line ->
      eprintf "[bot->%s] %s\n%!" player.desc line;
      String.strip line

let create ~player_id ~hand ~status ?(desc = "Player") ~exec_path () =
  let out_ch, in_ch, pid = spawn exec_path in
  let player =
    { player_id; hand; status; desc; exec_path; out_ch; in_ch; pid }
  in
  send player (Printf.sprintf "hello %d" player_id);
  let reply = read_reply player in
  if not (String.equal reply "ok") then
    failwithf "%s handshake failed %S" desc reply ();
  player

let player_id player = player.player_id
let hand player = player.hand
let status player = player.status
let desc player = player.desc

let set_status player status =
  send player (Printf.sprintf "status %s" (Player_status.to_string status));
  player.status <- status

let hand_string hand =
  match Hand.to_list hand with
  | [] -> "-"
  | dice ->
      dice
      |> List.map ~f:(fun d -> Int.to_string (Die.to_int d))
      |> String.concat ~sep:","

let set_hand player hand =
  send player (Printf.sprintf "hand %s" (hand_string hand));
  player.hand <- hand

let balance player = Hand.size player.hand

let moves_string bids_seen =
  match bids_seen with
  | None | Some [] -> "-"
  | Some bids ->
      bids |> List.rev
      |> List.map ~f:(fun (id, move) ->
          Printf.sprintf "%d:%s" id (Move.to_string move))
        (* id:call or id:bid:face:quantity *)
      |> String.concat ~sep:","

let get_bid ?bids_seen player =
  send player (Printf.sprintf "bid? %s" (moves_string bids_seen));
  let line = read_reply player in
  let tokens =
    String.split ~on:' ' line
    |> List.filter ~f:(fun s -> not (String.is_empty s))
  in
  match tokens with
  | [ "call" ] -> Move.Call
  | [ "bid"; quantity; face ] -> (
      match (Int.of_string_opt quantity, Int.of_string_opt face) with
      | Some quantity, Some face -> (
          match Die.from_int face with
          | Some face -> Move.Bid (Bid.create ~quantity ~face)
          | None -> failwithf "invalid face %d from %s" face player.desc ())
      | _ -> failwithf "unparseable numbers from %s: %S" player.desc line ())
  | _ -> failwithf "unparseable response from %s: %S" player.desc line ()

let tell_result player result =
  send player (Printf.sprintf "result %d" result)

let shutdown player =
  Out_channel.close player.out_ch;
  In_channel.close player.in_ch;
  ignore (Core_unix.waitpid_exn player.pid)

let to_string player =
  let hand_str = Hand.to_string player.hand in
  let status_str = Player_status.to_string player.status in
  Printf.sprintf "%s: %s, %s" player.desc hand_str status_str
