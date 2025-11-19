import React from 'react';
import { Box } from '@mui/material';

const Layout = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Layout;
