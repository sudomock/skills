### Call the hosted MCP tools

Names are grouped by the job they do. Family spellings such as
`render_psd_mockup` and `render_mockup` are the same tool.

| Job | Tools |
|-----|-------|
| Look around | `get_account`, `list_psd_mockups`, `list_photo_mockups` |
| Find a ready-made mockup | `search_ready_made_mockups` |
| Keep the library in order | `list_folders`, `create_folder`, `move_to_folder` |
| Inspect one template | `get_psd_mockup`, `get_photo_mockup`, `get_2d_mockup` |
| Fonts for text layers | `list_fonts` |
| Bring in a template | `upload_psd`, `create_photo_mockup`, `create_upload_url`, `upload_local_file` (local package only) |
| Render | `render_psd_mockup`, `render_photo_mockup`, `render_2d_print_area`, `render_2d_surface`, `render_video` |
| Edit a photo mockup | `update_photo_mockup_print_areas`, `delete_photo_mockup_surface` |
| Order a PSD | `create_image_to_psd_upload_url`, `create_image_to_psd_order`, `confirm_image_to_psd_order`, `list_image_to_psd_orders`, `get_image_to_psd_order`, `approve_image_to_psd_image`, `request_image_to_psd_image_changes`, `request_image_to_psd_revision` |
| Images | `remove_background` |
| Patterns | `check_seams`, `fix_seams` |
| Background work | `get_job`, `list_jobs`, `wait_for_job` |
| Callbacks | `create_webhook_endpoint`, `list_webhook_endpoints`, `update_webhook_endpoint`, `test_webhook_endpoint`, `send_webhook_test_event`, `list_webhook_deliveries`, `replay_webhook_delivery`, `replay_failed_webhook_deliveries`, `rotate_webhook_secret` |
| Housekeeping | `update_psd_mockup`, `delete_psd_mockup`, `delete_photo_mockup`, `delete_webhook_endpoint` |

There is no batch render tool. One call produces one output, and several
outputs mean several calls.
