import React, { useEffect, useState } from 'react';

function App() {
  const [users, setUsers] = useState([]);

  useEffect(() => {
    fetch('http://localhost:3001/api/users')
      .then(res => res.json())
      .then(data => setUsers(data));
  }, []);

  return (
    <div>
      <h1>Users List</h1>
      <ul>
        {users.map(u => <li key={u._id}>{u.name} - {u.email}</li>)}
      </ul>
    </div>
  );
}

export default App;

# API Endpoints

- `GET /api/users` : Get all users
- `POST /api/users` : Create a new user