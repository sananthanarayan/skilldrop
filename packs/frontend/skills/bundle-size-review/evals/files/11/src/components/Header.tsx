import { Link } from 'react-router-dom';
import { formatRange } from 'fleet-calendar';
import { useActiveBooking } from '../api/client';
import { formatNzd } from '../utils/money';

export function Header() {
  const booking = useActiveBooking();

  return (
    <header className="hdr">
      <Link to="/" className="hdr__logo">
        Kowhai Bikes
      </Link>
      <nav>
        <Link to="/fleet">Fleet</Link>
        <Link to="/bookings">Bookings</Link>
      </nav>
      {booking && (
        <Link to="/bookings" className="hdr__badge">
          {formatRange(booking.start, booking.end)} - {formatNzd(booking.totalCents)}
        </Link>
      )}
    </header>
  );
}
