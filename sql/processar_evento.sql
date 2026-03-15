DECLARE
    v_evento VARCHAR2(50) := :evento;
    v_setor  VARCHAR2(20) := :setor;
    v_fator  NUMBER(5,2);
    
    CURSOR c_ativos IS 
        SELECT id_ativo, preco_base 
        FROM TB_ATIVOS_GALACTICOS 
        WHERE setor = v_setor;
        
    v_id          TB_ATIVOS_GALACTICOS.id_ativo%TYPE;
    v_preco_atual TB_ATIVOS_GALACTICOS.preco_base%TYPE;
    v_novo_preco  NUMBER(10,2);
BEGIN
    IF v_evento = 'TEMPESTADE_RADIACAO' THEN
        v_fator := 1.30;
    ELSIF v_evento = 'DESCOBERTA_MINA' THEN
        v_fator := 0.80;
    ELSE
        v_fator := 1.00;
    END IF;

    OPEN c_ativos;
    LOOP
        FETCH c_ativos INTO v_id, v_preco_atual;
        EXIT WHEN c_ativos%NOTFOUND;
        
        v_novo_preco := v_preco_atual * v_fator;
        
        UPDATE TB_ATIVOS_GALACTICOS 
        SET preco_base = v_novo_preco 
        WHERE id_ativo = v_id;
    END LOOP;
    CLOSE c_ativos;
    
    COMMIT;
END;