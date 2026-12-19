import React from 'react';
import '@testing-library/jest-dom';
import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import Dealer from './Dealer';

afterEach(() => { jest.restoreAllMocks(); sessionStorage.clear(); });

test('loads dealer details and its reviews from the Django endpoints', async () => {
  jest.spyOn(global, 'fetch')
    .mockResolvedValueOnce({ ok: true, json: async () => ({ status: 200, dealer: [{ id: 7, full_name: 'Demo Motors', city: 'Austin', address: '1 Main St', zip: '73301', state: 'Texas' }] }) })
    .mockResolvedValueOnce({ ok: true, json: async () => ({ status: 200, reviews: [{ id: 11, name: 'Test User', review: 'Great service', car_make: 'Ford', car_model: 'Focus', car_year: 2020, sentiment: 'positive' }] }) });
  render(<MemoryRouter initialEntries={['/dealer/7']}><Routes><Route path='/dealer/:id' element={<Dealer />} /></Routes></MemoryRouter>);
  expect(await screen.findByText('Demo Motors')).toBeInTheDocument();
  expect(await screen.findByText('Great service')).toBeInTheDocument();
  expect(global.fetch.mock.calls.map(([url]) => url)).toEqual(['/djangoapp/dealer/7', '/djangoapp/reviews/dealer/7']);
});
