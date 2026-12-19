import React from 'react';
import '@testing-library/jest-dom';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Dealers from './Dealers';

const response = (dealers) => ({
  ok: true,
  status: 200,
  json: async () => ({ status: 200, dealers }),
});

const texasDealers = [
  { id: 1, state: 'Texas', full_name: 'Austin Motors', city: 'Austin', address: '1 Main St', zip: '73301' },
];
const californiaDealers = [
  { id: 2, state: 'California', full_name: 'LA Motors', city: 'Los Angeles', address: '2 Main St', zip: '90001' },
];

afterEach(() => {
  jest.restoreAllMocks();
  delete window.sessionStorage.username;
});

test('lists dealerships and filters repeatedly without corrupting the endpoint', async () => {
  const fetchMock = jest.spyOn(global, 'fetch')
    .mockResolvedValueOnce(response([...texasDealers, ...californiaDealers]))
    .mockResolvedValueOnce(response(texasDealers))
    .mockResolvedValueOnce(response(californiaDealers))
    .mockResolvedValueOnce(response([...texasDealers, ...californiaDealers]));

  render(<MemoryRouter><Dealers /></MemoryRouter>);

  expect(await screen.findByText('Austin Motors')).toBeInTheDocument();
  expect(screen.getByText('LA Motors')).toBeInTheDocument();

  const stateSelect = screen.getByRole('combobox');
  fireEvent.change(stateSelect, { target: { value: 'Texas' } });
  expect(await screen.findByText('Austin Motors')).toBeInTheDocument();
  await waitFor(() => expect(screen.queryByText('LA Motors')).not.toBeInTheDocument());

  fireEvent.change(stateSelect, { target: { value: 'California' } });
  expect(await screen.findByText('LA Motors')).toBeInTheDocument();
  await waitFor(() => expect(screen.queryByText('Austin Motors')).not.toBeInTheDocument());

  fireEvent.change(stateSelect, { target: { value: 'All' } });
  expect(await screen.findByText('Austin Motors')).toBeInTheDocument();
  expect(screen.getByText('LA Motors')).toBeInTheDocument();

  expect(fetchMock.mock.calls.map(([url]) => url)).toEqual([
    '/djangoapp/get_dealers',
    '/djangoapp/get_dealers/Texas',
    '/djangoapp/get_dealers/California',
    '/djangoapp/get_dealers',
  ]);
});
