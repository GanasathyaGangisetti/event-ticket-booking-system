
import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav className="bg-white shadow-md px-8 py-4 flex justify-between items-center">
      <Link to="/" className="text-2xl font-bold text-blue-600">
        EventHub
      </Link>

      <div className="flex gap-6 items-center">
        <Link to="/" className="text-gray-700 hover:text-blue-600">
          Events
        </Link>

        <Link to="/bookings" className="text-gray-700 hover:text-blue-600">
          My Bookings
        </Link>

        <Link
          to="/login"
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          Login
        </Link>
      </div>
    </nav>
  );
}

export default Navbar;
