import { LightningElement, api } from 'lwc';

export default class OrgRecordCard extends LightningElement {
    @api title;
    @api subtitle;
    @api iconName = 'standard:record';
    @api recordId;

    get recordUrl() {
        return this.recordId ? '/' + this.recordId : null;
    }
}
