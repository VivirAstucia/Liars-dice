open! Core
open Liar_Dice

let run ~seed ~no_of_players ~initial_balance ~player_paths () =
  if List.length player_paths <> no_of_players then
    failwith "Enter location of all player executables";
  let seed = Option.value seed ~default:(Random.int Int.max_value) in
  let game =
    Game.create ~seed ~no_of_players ~initial_balance ~player_paths ()
  in
  let winner = Game.run game in
  printf "%s wins!\n%!" (Player.desc winner)

let command =
  Command.basic ~summary:"Liar's Dice Game Engine"
    (let%map_open.Command seed =
       flag "-seed" (optional int) ~doc:"Seed (random if not passed)"
     and no_of_players =
       flag "-player-cnt"
         (optional_with_default 2 int)
         ~doc:"No of players (default = 2)"
     and initial_balance =
       flag "-dice-cnt"
         (optional_with_default 1 int)
         ~doc:"No of dice per player (default = 1)"
     and player_paths =
       flag "-player-paths" (listed string) ~doc:"Paths to player executables"
     in
     fun () -> run ~seed ~no_of_players ~initial_balance ~player_paths ())

let () = Command_unix.run command
