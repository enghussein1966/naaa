import React from 'react';
import { Box } from '@mui/material';

const Navbar = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Navbar;
