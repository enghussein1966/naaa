import React from 'react';
import { Box } from '@mui/material';

const ImageViewer = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default ImageViewer;
