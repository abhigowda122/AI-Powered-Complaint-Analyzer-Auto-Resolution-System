import React from 'react';
import { Link } from 'react-router-dom';
import { FaRobot, FaBolt, FaChartLine, FaHeadset } from 'react-icons/fa';

const Home = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <FaRobot className="text-3xl text-indigo-600" />
            <h1 className="text-2xl font-bold text-gray-800">AI Complaint Resolver</h1>
          </div>
          <div className="space-x-4">
            <Link to="/login" className="text-gray-600 hover:text-indigo-600">Login</Link>
            <Link to="/register" className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700">
              Get Started
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="container mx-auto px-4 py-20 text-center">
        <h2 className="text-5xl font-bold text-gray-900 mb-6">
          AI-Powered Complaint Resolution
        </h2>
        <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
          Submit complaints via text, voice, or image. Our AI automatically classifies, 
          analyzes sentiment, and routes to the right department for instant resolution.
        </p>
        <div className="space-x-4">
          <Link 
            to="/complaint/new" 
            className="bg-indigo-600 text-white px-8 py-3 rounded-lg text-lg hover:bg-indigo-700 inline-block"
          >
            Submit Complaint
          </Link>
          <Link 
            to="/dashboard" 
            className="bg-white text-indigo-600 px-8 py-3 rounded-lg text-lg hover:bg-gray-50 inline-block border-2 border-indigo-600"
          >
            Track Status
          </Link>
        </div>
      </section>

      {/* Features */}
      <section className="container mx-auto px-4 py-16">
        <h3 className="text-3xl font-bold text-center text-gray-900 mb-12">Key Features</h3>
        <div className="grid md:grid-cols-4 gap-8">
          <FeatureCard 
            icon={<FaRobot />}
            title="AI Classification"
            description="Automatic categorization into 15+ complaint types using NLP"
          />
          <FeatureCard 
            icon={<FaBolt />}
            title="Instant Analysis"
            description="Real-time sentiment analysis and severity detection"
          />
          <FeatureCard 
            icon={<FaChartLine />}
            title="Analytics Dashboard"
            description="Visual insights and performance metrics for admins"
          />
          <FeatureCard 
            icon={<FaHeadset />}
            title="Auto-Resolution"
            description="AI-generated responses and action plans"
          />
        </div>
      </section>

      {/* Stats */}
      <section className="bg-indigo-600 text-white py-16">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <StatCard number="10,000+" label="Complaints Resolved" />
            <StatCard number="92%" label="Classification Accuracy" />
            <StatCard number="24h" label="Avg Resolution Time" />
            <StatCard number="95%" label="Customer Satisfaction" />
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="container mx-auto px-4 py-16">
        <h3 className="text-3xl font-bold text-center text-gray-900 mb-12">How It Works</h3>
        <div className="grid md:grid-cols-3 gap-8">
          <StepCard 
            number="1"
            title="Submit Complaint"
            description="Use text, voice, or upload an image of your issue"
          />
          <StepCard 
            number="2"
            title="AI Processing"
            description="Our AI analyzes, categorizes, and determines priority"
          />
          <StepCard 
            number="3"
            title="Auto-Resolution"
            description="Complaint is routed to the right team with instant response"
          />
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-8">
        <div className="container mx-auto px-4 text-center">
          <p>&copy; 2024 AI Complaint Resolution System. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

const FeatureCard = ({ icon, title, description }) => (
  <div className="bg-white p-6 rounded-xl shadow-lg hover:shadow-xl transition">
    <div className="text-4xl text-indigo-600 mb-4">{icon}</div>
    <h4 className="text-xl font-bold text-gray-900 mb-2">{title}</h4>
    <p className="text-gray-600">{description}</p>
  </div>
);

const StatCard = ({ number, label }) => (
  <div>
    <div className="text-4xl font-bold mb-2">{number}</div>
    <div className="text-indigo-200">{label}</div>
  </div>
);

const StepCard = ({ number, title, description }) => (
  <div className="text-center">
    <div className="w-16 h-16 bg-indigo-600 text-white rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
      {number}
    </div>
    <h4 className="text-xl font-bold text-gray-900 mb-2">{title}</h4>
    <p className="text-gray-600">{description}</p>
  </div>
);

export default Home;
