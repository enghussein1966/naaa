import React from 'react';
import { Box } from '@mui/material';

const Table = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Table;
