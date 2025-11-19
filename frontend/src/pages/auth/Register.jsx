import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const Register = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          التسجيل
        </Typography>
        <Typography variant="body1" color="text.secondary">
          صفحة التسجيل
        </Typography>
      </Box>
    </Container>
  );
};

export default Register;
