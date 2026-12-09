import { mutationOptions } from "@tanstack/react-query";
import { actions } from "../api";
import type { Token } from "./types";


export const tokensQueries = {
    all: () => ["accessToken"] as const,
    new: () =>
        mutationOptions({
            mutationFn: actions.login<Token>,
            onSuccess: (response)=> localStorage.setItem("accessToken", JSON.stringify(response.data?.accessToken)),
        }),
    delete: () =>
        mutationOptions({
            mutationFn: actions.logout,
            onSuccess: ()=>localStorage.removeItem("accessToken"),
        }),
};
