
import { useEffect, useState } from "react";

const API_URL = "http://127.0.0.1:8000";

function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [cancellingId, setCancellingId] = useState(null);

  const fetchBookings = async () => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      setError("Please login to view your bookings.");
      setLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_URL}/api/bookings/me`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load bookings");
      }

      setBookings(data);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  const handleCancel = async (bookingId) => {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmed) return;

    const token = localStorage.getItem("access_token");

    setCancellingId(bookingId);
    setMessage("");
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/api/bookings/${bookingId}/cancel`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail || "Cancellation failed")
        );
      }

      setMessage(
        `Booking #${bookingId} cancelled successfully!`
      );

      // Refresh bookings after cancellation.
      await fetchBookings();
    } catch (err) {
      setError(err.message);
    } finally {
      setCancellingId(null);
    }
  };

  if (loading) {
    return <p className="p-8">Loading your bookings...</p>;
  }

  return (
    <main className="max-w-6xl mx-auto p-8">
      <h2 className="text-3xl font-bold mb-2">
        My Bookings
      </h2>

      <p className="text-gray-500 mb-8">
        View and manage your event ticket bookings.
      </p>

      {message && (
        <p className="mb-5 p-3 bg-green-100 text-green-700 rounded-lg">
          {message}
        </p>
      )}

      {error && (
        <p className="mb-5 p-3 bg-red-100 text-red-700 rounded-lg">
          {error}
        </p>
      )}

      {bookings.length === 0 ? (
        <p className="text-gray-600">
          You haven't booked any events yet.
        </p>
      ) : (
        <div className="overflow-x-auto bg-white rounded-xl shadow-md">
          <table className="w-full text-left">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-4">Booking ID</th>
                <th className="p-4">Event ID</th>
                <th className="p-4">Tickets</th>
                <th className="p-4">Total Price</th>
                <th className="p-4">Booking Date</th>
                <th className="p-4">Status</th>
                <th className="p-4">Action</th>
              </tr>
            </thead>

            <tbody>
              {bookings.map((booking) => (
                <tr key={booking.id} className="border-t">
                  <td className="p-4">{booking.id}</td>

                  <td className="p-4">
                    {booking.event_id}
                  </td>

                  <td className="p-4">
                    {booking.tickets}
                  </td>

                  <td className="p-4 font-semibold">
                    ₹{booking.total_price}
                  </td>

                  <td className="p-4">
                    {new Date(
                      booking.booking_datetime
                    ).toLocaleString()}
                  </td>

                  <td className="p-4">
                    <span
                      className={`px-3 py-1 rounded-full text-sm ${
                        booking.status === "confirmed"
                          ? "bg-green-100 text-green-700"
                          : "bg-red-100 text-red-700"
                      }`}
                    >
                      {booking.status}
                    </span>
                  </td>

                  <td className="p-4">
                    {booking.status === "confirmed" ? (
                      <button
                        onClick={() => handleCancel(booking.id)}
                        disabled={cancellingId === booking.id}
                        className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 disabled:bg-gray-400"
                      >
                        {cancellingId === booking.id
                          ? "Cancelling..."
                          : "Cancel Booking"}
                      </button>
                    ) : (
                      <span className="text-gray-500">
                        Not available
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}

export default MyBookings;
