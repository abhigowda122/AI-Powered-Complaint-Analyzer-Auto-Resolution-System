import React from 'react';
import { useParams } from 'react-router-dom';

const ComplaintTracker = () => {
  const { id } = useParams();
  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <h1 className="text-3xl font-bold mb-6">Track Complaint: {id}</h1>
      <p>Tracking interface here</p>
    </div>
  );
};
export default ComplaintTracker;
