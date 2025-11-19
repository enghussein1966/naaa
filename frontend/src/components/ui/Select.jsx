import React from 'react';
import { Box } from '@mui/material';

const Select = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Select;
