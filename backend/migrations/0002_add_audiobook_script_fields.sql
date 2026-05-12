ALTER TABLE conversions
ADD COLUMN IF NOT EXISTS script_mode VARCHAR(20) DEFAULT 'audiobook';

ALTER TABLE conversions
ADD COLUMN IF NOT EXISTS formatted_script TEXT;

ALTER TABLE conversions
ADD COLUMN IF NOT EXISTS formatting_status VARCHAR(20) DEFAULT 'pending';

ALTER TABLE conversions
ADD COLUMN IF NOT EXISTS formatting_error_message TEXT;

UPDATE conversions
SET script_mode = COALESCE(script_mode, 'audiobook'),
    formatting_status = COALESCE(formatting_status, CASE
        WHEN status = 'done' THEN 'formatted'
        WHEN status = 'failed' THEN 'failed'
        ELSE 'pending'
    END);

ALTER TABLE conversions
ALTER COLUMN script_mode SET NOT NULL;

ALTER TABLE conversions
ALTER COLUMN formatting_status SET NOT NULL;
