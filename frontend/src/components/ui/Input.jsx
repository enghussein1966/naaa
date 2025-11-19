import React from 'react';
import { Box } from '@mui/material';

const Input = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Input;
