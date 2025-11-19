import React from 'react';
import { Box } from '@mui/material';

const Sidebar = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Sidebar;
