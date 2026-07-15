import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { LayoutDashboard, Users, BrainCircuit, LogOut, FileText } from 'lucide-react';
import ChatWidget from './ChatWidget';

const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const role = localStorage.getItem('role');

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    navigate('/login');
  };

  const navItems = [
    { name: 'Dashboard', path: '/', icon: <LayoutDashboard size={20} /> },
    { name: 'Students', path: '/students', icon: <Users size={20} /> },
    { name: 'Prediction', path: '/prediction', icon: <BrainCircuit size={20} /> },
  ];

  return (
    <div className="w-64 bg-white shadow-xl h-screen flex flex-col fixed left-0 top-0">
      <div className="p-6 flex items-center space-x-3">
        <div className="bg-primary-600 p-2 rounded-lg text-white">
          <BrainCircuit size={24} />
        </div>
        <h1 className="text-xl font-bold text-gray-800 tracking-tight">AI Predictor</h1>
      </div>

      <nav className="flex-1 mt-6 px-4 space-y-2">
        {navItems.map((item) => (
          <Link
            key={item.name}
            to={item.path}
            className={`flex items-center space-x-3 px-4 py-3 rounded-xl transition-all duration-200 ${
              location.pathname === item.path
                ? 'bg-primary-50 text-primary-600 font-semibold'
                : 'text-gray-600 hover:bg-gray-50 hover:text-primary-600'
            }`}
          >
            {item.icon}
            <span>{item.name}</span>
          </Link>
        ))}
      </nav>

      <div className="p-4 border-t">
        <button
          onClick={handleLogout}
          className="flex items-center space-x-3 text-red-500 hover:bg-red-50 w-full px-4 py-3 rounded-xl transition-all duration-200"
        >
          <LogOut size={20} />
          <span>Logout</span>
        </button>
      </div>
    </div>
  );
};

const Layout = () => {
  return (
    <div className="flex bg-gray-50 min-h-screen relative">
      <Sidebar />
      <main className="flex-1 ml-64 p-8 overflow-y-auto max-h-screen">
        <Outlet />
      </main>
      <ChatWidget />
    </div>
  );
};

export default Layout;
