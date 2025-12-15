import React from 'react';
import { Link } from 'react-router-dom';

const UserDashboard = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-3xl font-bold mb-6">User Dashboard</h1>
      <Link to="/complaint/new" className="bg-indigo-600 text-white px-6 py-3 rounded-lg">
        Submit New Complaint
      </Link>
    </div>
  );
};
export default UserDashboard;
