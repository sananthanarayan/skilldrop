import { lazy, Suspense } from 'react';
import { createBrowserRouter } from 'react-router-dom';
import { Layout } from './components/Layout';
import { Home } from './pages/Home';
import { Fleet } from './pages/Fleet';

// heavy pages are split out
const Bookings = lazy(() => import('./pages/Bookings'));
const Admin = lazy(() => import('./pages/Admin'));

const wait = (el: JSX.Element) => <Suspense fallback={<p>Loading...</p>}>{el}</Suspense>;

export const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { path: '/', element: <Home /> },
      { path: '/fleet', element: <Fleet /> },
      { path: '/bookings', element: wait(<Bookings />) },
      { path: '/admin', element: wait(<Admin />) },
    ],
  },
]);
