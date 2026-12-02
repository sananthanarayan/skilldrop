import { debounce, groupBy, sumBy } from 'lodash';

const nok = new Intl.NumberFormat('nb-NO', { style: 'currency', currency: 'NOK' });

export const formatNok = (ore) => nok.format(ore / 100);

// [{ passengerType: 'adult', priceOre: 24900 }, ...] -> [{ type: 'adult', total: 49800 }]
export function totalByPassengerType(lines) {
  const groups = groupBy(lines, 'passengerType');
  return Object.keys(groups).map((type) => ({
    type,
    total: sumBy(groups[type], 'priceOre'),
  }));
}

export const debouncedSearch = (fn) => debounce(fn, 250);
