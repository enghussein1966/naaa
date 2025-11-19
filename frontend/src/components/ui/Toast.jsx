import React from 'react';
import { Box } from '@mui/material';

const Toast = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Toast;
