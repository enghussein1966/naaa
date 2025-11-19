import React from 'react';
import { Box, Typography, Container } from '@mui/material';

const ResetPassword = () => {
  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" gutterBottom>
          إعادة تعيين كلمة المرور
        </Typography>
        <Typography variant="body1" color="text.secondary">
          صفحة إعادة تعيين كلمة المرور
        </Typography>
      </Box>
    </Container>
  );
};

export default ResetPassword;
