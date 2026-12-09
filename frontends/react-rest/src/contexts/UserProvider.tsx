import React, { useCallback } from 'react';
import { UserContext } from './UserContext';
import { useMutation, useQuery } from '@tanstack/react-query';
import { tokensQueries } from '../services/tokens/queries';
import { meQueries } from '../services/me/queries';


export default function UserProvider({ children }: React.PropsWithChildren<{}>) {
	const user = useQuery(meQueries.me());
	const currentUser = user ? user: null;
	const newToken = useMutation(tokensQueries.new());
	const deleteToken = useMutation(tokensQueries.delete());

	const login = useCallback(async (username: string, password: string) => {
		newToken.mutate({username:username, password:password});
	}, []);

	const logout = useCallback(async () => {
    	deleteToken.mutate();
  	}, []);

  return (
    <UserContext value={{ currentUser, login, logout }}>
      {children}
    </UserContext>
  );
}
