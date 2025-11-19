import React from 'react';
import { Box } from '@mui/material';

const FileUpload = ({ children, ...props }) => {
  return (
    <Box {...props}>
      {children}
    </Box>
  );
};

export default FileUpload;
