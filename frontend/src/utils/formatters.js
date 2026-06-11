export const formatNumber = (num) => {
  return new Intl.NumberFormat().format(num);
};

export const formatCurrency = (amount) => {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount);
};
