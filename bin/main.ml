open! Core
open Liar_Dice

let run ~seed ~no_of_players ~initial_balance () =
  let game =
    Game.create ?seed ~no_of_players ~initial_balance ()
  in
  let winner = Game.run game in
  printf "%s wins!\n%!" (Player.desc winner)

let command =
  Command.basic
    ~summary:"Liar's Dice OCaml impl."
    (let%map_open.Command seed =
       flag "-seed" (optional int) ~doc:"Seed (default = 42)"
     and no_of_players =
       flag
         "-player-cnt"
         (optional_with_default 2 int)
         ~doc:"No of players (default = 2)"
     and initial_balance =
       flag "-dice-cnt" (optional_with_default 1 int) ~doc:"No of dice per player (default = 1)"
     in
     fun () -> run ~seed ~no_of_players ~initial_balance ())

let () = Command_unix.run command
