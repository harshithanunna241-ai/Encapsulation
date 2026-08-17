import { LightningElement, wire } from 'lwc';
import getOrgRecordCounts from '@salesforce/apex/OrgRecordCollectorHandler.getOrgRecordCounts';

export default class OrgRecordStats extends LightningElement {
    accountCount = 0;
    contactCount = 0;
    opportunityCount = 0;
    error;

    @wire(getOrgRecordCounts)
    wiredCounts({ data, error }) {
        if (data) {
            this.accountCount = data.accounts || 0;
            this.contactCount = data.contacts || 0;
            this.opportunityCount = data.opportunities || 0;
            this.error = undefined;
        } else if (error) {
            this.error = this.reduceError(error);
        }
    }

    get totalCount() {
        return this.accountCount + this.contactCount + this.opportunityCount;
    }

    reduceError(error) {
        if (Array.isArray(error.body)) {
            return error.body.map((e) => e.message).join(', ');
        }
        if (error.body && error.body.message) {
            return error.body.message;
        }
        return error.message || 'Unknown error';
    }
}
