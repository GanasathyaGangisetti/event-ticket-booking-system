
import { Link, useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();

  const token = localStorage.getItem("access_token");

  let userRole = null;

  // Read the user's role from the JWT token
  if (token) {
    try {
      const payload = JSON.parse(
        atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))
      );

      if (payload.exp * 1000 > Date.now()) {
        userRole = payload.role;
      }
    } catch {
      userRole = null;
    }
  }

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    navigate("/login");
    window.location.reload();
  };

  return (
    <nav className="bg-white shadow-md px-8 py-4 flex justify-between items-center">
      <Link to="/" className="text-2xl font-bold text-blue-600">
        EventHub
      </Link>

      <div className="flex gap-6 items-center">
        <Link to="/" className="text-gray-700 hover:text-blue-600">
          Events
        </Link>

        {token && (
          <Link
            to="/bookings"
            className="text-gray-700 hover:text-blue-600"
          >
            My Bookings
          </Link>
        )}

        {/* Show Admin Dashboard only to admins */}
        {userRole === "admin" && (
          <Link
            to="/admin"
            className="text-indigo-600 font-semibold hover:text-indigo-800"
          >
            Admin Dashboard
          </Link>
        )}

        {/* Show user role */}
        {userRole && (
          <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm font-semibold">
            {userRole === "admin" ? "Admin" : "User"}
          </span>
        )}

        {token ? (
          <button
            onClick={handleLogout}
            className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700"
          >
            Logout
          </button>
        ) : (
          <Link
            to="/login"
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
          >
            Login
          </Link>
        )}
      </div>
    </nav>
  );
}

export default Navbar;
