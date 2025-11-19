import React from 'react';
import { Box } from '@mui/material';

const Footer = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Footer;
