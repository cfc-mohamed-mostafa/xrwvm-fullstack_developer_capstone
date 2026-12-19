import React from 'react';
import '@testing-library/jest-dom';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import PostReview from './PostReview';

const setup = (postResponse) => {
  sessionStorage.setItem('username', 'demo-user');
  jest.spyOn(global, 'fetch')
    .mockResolvedValueOnce({ ok: true, json: async () => ({ status: 200, dealer: [{ id: 7, full_name: 'Demo Motors' }] }) })
    .mockResolvedValueOnce({ ok: true, json: async () => ({ CarModels: [{ CarMake: 'Ford', CarModel: 'Focus' }] }) })
    .mockResolvedValueOnce(postResponse);
  render(<MemoryRouter initialEntries={['/postreview/7']}><Routes><Route path='/postreview/:id' element={<PostReview />} /></Routes></MemoryRouter>);
};
const completeForm = async () => {
  await screen.findByText('Demo Motors');
  fireEvent.change(screen.getByLabelText('Your review'), { target: { value: 'Excellent service' } });
  fireEvent.change(screen.getByLabelText(/Purchase Date/), { target: { value: '2026-12-01' } });
  fireEvent.change(screen.getByRole('combobox'), { target: { value: 'Ford Focus' } });
  fireEvent.change(screen.getByLabelText(/Car Year/), { target: { value: '2020' } });
  fireEvent.click(screen.getByRole('button', { name: 'Post Review' }));
};
afterEach(() => { jest.restoreAllMocks(); sessionStorage.clear(); });

test('posts the review to Django and reports success without claiming persistence', async () => {
  setup({ ok: true, json: async () => ({ status: 200, review: { id: 22 } }) });
  await completeForm();
  expect(await screen.findByRole('status')).toHaveTextContent('Review submitted successfully.');
  await waitFor(() => expect(global.fetch).toHaveBeenCalledTimes(3));
  const [url, options] = global.fetch.mock.calls[2];
  expect(url).toBe('/djangoapp/add_review');
  expect(options.method).toBe('POST');
  expect(JSON.parse(options.body)).toMatchObject({ name: 'demo-user', dealership: '7', review: 'Excellent service', car_make: 'Ford', car_model: 'Focus', car_year: '2020' });
});

test('reports a failed Django submission', async () => {
  setup({ ok: false, status: 502, json: async () => ({ status: 502, message: 'Error in posting review' }) });
  await completeForm();
  expect(await screen.findByRole('status')).toHaveTextContent('Error in posting review');
  expect(global.fetch.mock.calls[2][0]).toBe('/djangoapp/add_review');
});
