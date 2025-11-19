import React from 'react';
import { Box } from '@mui/material';

const LoadingSpinner = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default LoadingSpinner;
