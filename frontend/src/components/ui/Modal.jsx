import React from 'react';
import { Box } from '@mui/material';

const Modal = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default Modal;
