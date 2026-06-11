export const checkQuerySafety = (sql) => {
  const forbiddenKeywords = ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 'TRUNCATE', 'CREATE', 'GRANT', 'REVOKE'];
  const upperSql = sql.toUpperCase();
  for (const keyword of forbiddenKeywords) {
    if (new RegExp(`\\b${keyword}\\b`).test(upperSql)) {
      return {
        safe: false,
        reason: `Forbidden DDL/DML keyword "${keyword}" detected.`
      };
    }
  }
  return { safe: true };
};
