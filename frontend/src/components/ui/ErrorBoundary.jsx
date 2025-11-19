import React from 'react';
import { Box } from '@mui/material';

const ErrorBoundary = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default ErrorBoundary;
