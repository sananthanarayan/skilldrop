import { useState } from 'react';
import { Calendar } from 'fleet-calendar';
import 'fleet-calendar/dist/styles.css';
import { RangePicker } from '../components/RangePicker';
import { useBookings } from '../api/client';

export default function Bookings() {
  const [range, setRange] = useState<[Date, Date] | null>(null);
  const { events } = useBookings(range);

  return (
    <section>
      <h1>Bookings</h1>
      <RangePicker value={range} onChange={setRange} />
      <Calendar events={events} onSelect={(ev) => console.log(ev)} />
    </section>
  );
}
