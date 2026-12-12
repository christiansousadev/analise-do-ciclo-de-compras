WITH marcos AS (
    SELECT pedido_id, MAX(pos) AS ultimo,
           MAX(CASE pos WHEN 0 THEN instante END) AS abertura,
           MAX(CASE pos WHEN 1 THEN instante END) AS aprovacao,
           MAX(CASE pos WHEN 2 THEN instante END) AS despacho,
           MAX(CASE pos WHEN 3 THEN instante END) AS entrega,
           MAX(CASE pos WHEN 4 THEN instante END) AS fechamento
    FROM eventos GROUP BY pedido_id
)
SELECT pedido_id, ultimo, (aprovacao-abertura)/3600.0, (despacho-aprovacao)/3600.0,
       (entrega-despacho)/3600.0, (fechamento-entrega)/3600.0, (fechamento-abertura)/3600.0
FROM marcos ORDER BY pedido_id
