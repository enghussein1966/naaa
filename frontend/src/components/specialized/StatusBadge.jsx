import React from 'react';
import { Box } from '@mui/material';

const StatusBadge = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default StatusBadge;
