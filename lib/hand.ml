open! Core

type t = Die.t list

let create rnd count =
  List.init count ~f:(fun _ -> Die.roll rnd)

let add_die die hand = die :: hand

let remove_die hand = List.tl_exn hand

let size hand = List.length hand

let count_face hand face = List.count hand ~f:(fun d -> Die.equal d face)

let to_string hand =
  hand |> List.map ~f:(fun x -> (Int.to_string (Die.to_int x))) |> String.concat ~sep:", "

let to_list hand = hand
