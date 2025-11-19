import React from 'react';
import { Box } from '@mui/material';

const ChartWrapper = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default ChartWrapper;
