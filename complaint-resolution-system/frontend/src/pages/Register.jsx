import React from 'react';
import { Link } from 'react-router-dom';

const Register = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full bg-white p-8 rounded-xl shadow-lg">
        <h2 className="text-3xl font-bold mb-6">Register</h2>
        <p>Registration form here. See Login.jsx for reference.</p>
        <Link to="/login" className="text-indigo-600">Already have account? Login</Link>
      </div>
    </div>
  );
};
export default Register;
