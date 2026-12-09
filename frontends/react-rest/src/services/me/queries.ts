import { queryOptions } from "@tanstack/react-query";
import { actions } from "../api";
import type { User } from "../users/types";

export const meQueries = {
    one: () => ["me"] as const,
    me: () =>
        queryOptions({
            queryKey: [...meQueries.one()] as const,
            queryFn: () => actions.getAll<User>("me/")
        }),
};
